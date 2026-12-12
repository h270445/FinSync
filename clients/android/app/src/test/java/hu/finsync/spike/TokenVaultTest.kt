package hu.finsync.spike

import android.content.SharedPreferences
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import javax.crypto.KeyGenerator

/** Where the token is kept: encrypted only, an old plain copy moved over, an unreadable value forgotten. */
class TokenVaultTest {
    private val key = KeyGenerator.getInstance("AES").apply { init(256) }.generateKey()
    private val prefs = MemoryPreferences()
    private val vault = TokenVault(prefs, TokenCipher({ key }, JavaBase64))
    private val token = "fs_" + "B".repeat(43)

    @Test
    fun theTokenIsStoredEncryptedOnly() {
        vault.token = "  $token "
        assertEquals(token, vault.token)
        assertFalse(prefs.values.values.any { it.toString().contains("fs_") })
        assertEquals("fs_BBBBB…", vault.shownPrefix())
    }

    @Test
    fun aPlainTokenFromAnOlderVersionIsEncryptedOnFirstRead() {
        prefs.edit().putString("token", token).apply()
        assertEquals(token, vault.token)
        assertFalse(prefs.contains("token"))
        assertTrue(prefs.contains("token_encrypted"))
        assertEquals(token, vault.token)
    }

    @Test
    fun anUnreadableValueIsForgotten() {
        vault.token = token
        val otherKey = KeyGenerator.getInstance("AES").apply { init(256) }.generateKey()
        val afterKeyLoss = TokenVault(prefs, TokenCipher({ otherKey }, JavaBase64))
        assertEquals("", afterKeyLoss.token)
        assertFalse(prefs.contains("token_encrypted"))
        assertNull(afterKeyLoss.shownPrefix())
    }

    @Test
    fun anEmptyTokenRemovesTheSavedOne() {
        vault.token = token
        vault.token = ""
        assertEquals("", vault.token)
        assertTrue(prefs.values.isEmpty())
    }
}

/** A SharedPreferences in memory; only what TokenVault uses is implemented. */
class MemoryPreferences : SharedPreferences {
    val values = mutableMapOf<String, Any?>()

    override fun getAll(): MutableMap<String, *> = values
    override fun getString(key: String, defValue: String?): String? = values[key] as String? ?: defValue
    override fun getStringSet(key: String, defValues: MutableSet<String>?): MutableSet<String>? = defValues
    override fun getInt(key: String, defValue: Int): Int = values[key] as Int? ?: defValue
    override fun getLong(key: String, defValue: Long): Long = defValue
    override fun getFloat(key: String, defValue: Float): Float = defValue
    override fun getBoolean(key: String, defValue: Boolean): Boolean = defValue
    override fun contains(key: String): Boolean = key in values
    override fun registerOnSharedPreferenceChangeListener(listener: SharedPreferences.OnSharedPreferenceChangeListener?) {}
    override fun unregisterOnSharedPreferenceChangeListener(listener: SharedPreferences.OnSharedPreferenceChangeListener?) {}

    override fun edit(): SharedPreferences.Editor = MemoryEditor()

    private inner class MemoryEditor : SharedPreferences.Editor {
        private val changes = mutableMapOf<String, Any?>()
        private val removed = mutableSetOf<String>()

        private fun change(key: String, value: Any?): SharedPreferences.Editor {
            changes[key] = value
            return this
        }

        override fun putString(key: String, value: String?) = change(key, value)
        override fun putStringSet(key: String, values: MutableSet<String>?) = change(key, values)
        override fun putInt(key: String, value: Int) = change(key, value)
        override fun putLong(key: String, value: Long) = change(key, value)
        override fun putFloat(key: String, value: Float) = change(key, value)
        override fun putBoolean(key: String, value: Boolean) = change(key, value)

        override fun remove(key: String): SharedPreferences.Editor {
            removed += key
            changes.remove(key)
            return this
        }

        override fun clear(): SharedPreferences.Editor {
            removed += values.keys
            return this
        }

        override fun commit(): Boolean {
            apply()
            return true
        }

        override fun apply() {
            removed.forEach { values.remove(it) }
            values.putAll(changes)
        }
    }
}
