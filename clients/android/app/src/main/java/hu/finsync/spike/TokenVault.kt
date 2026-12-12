package hu.finsync.spike

import android.content.SharedPreferences
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey

/**
 * Keeps the member's API token encrypted in the app's preferences (supervisor, 2026-12-01).
 *
 * The token is encrypted with AES-256-GCM under a key that lives in the Android Keystore and never
 * leaves it (hardware-backed where the phone has it), so a copy of the preferences file alone, for
 * example from a rooted phone or a file-level backup, does not give the token away. Backups are also
 * off (`android:allowBackup="false"`). A token saved in plain text by an older version is encrypted
 * and the plain copy removed the first time it is read.
 *
 * If the key is gone (the app's data was partly restored or the Keystore was reset) the stored value
 * cannot be read: the vault forgets it and the screen asks for the token again, which is safer than
 * keeping an unreadable secret. See docs/architecture/security-and-privacy.md and ADR 0009 (API tokens).
 */
class TokenVault(
    private val prefs: SharedPreferences,
    private val cipher: TokenCipher = TokenCipher(::keystoreKey, AndroidBase64),
) {
    var token: String
        get() {
            prefs.getString(LEGACY_KEY, null)?.let { plain ->
                token = plain // Encrypts it and drops the plain copy.
                return plain.trim()
            }
            val stored = prefs.getString(ENCRYPTED_KEY, null) ?: return ""
            return cipher.decrypt(stored) ?: run {
                prefs.edit().remove(ENCRYPTED_KEY).apply()
                ""
            }
        }
        set(value) {
            val token = value.trim()
            val edit = prefs.edit().remove(LEGACY_KEY)
            if (token.isEmpty()) edit.remove(ENCRYPTED_KEY) else edit.putString(ENCRYPTED_KEY, cipher.encrypt(token))
            edit.apply()
        }

    /** The first characters of the saved token, safe to show on the screen (the server shows the same, W8). */
    fun shownPrefix(): String? = token.takeIf { it.isNotEmpty() }?.let { it.take(SHOWN_PREFIX) + "…" }

    companion object {
        private const val LEGACY_KEY = "token"
        private const val ENCRYPTED_KEY = "token_encrypted"
        private const val SHOWN_PREFIX = 8
        private const val KEY_ALIAS = "finsync-api-token"

        /** The app's AES key in the Android Keystore, created on first use. */
        fun keystoreKey(): SecretKey {
            val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
            (store.getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }
            val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
            generator.init(
                KeyGenParameterSpec.Builder(KEY_ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                    .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                    .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                    .setKeySize(256)
                    .build(),
            )
            return generator.generateKey()
        }
    }
}

/** android.util.Base64 for [TokenCipher] on the phone. */
object AndroidBase64 : Base64Codec {
    override fun encode(bytes: ByteArray): String = Base64.encodeToString(bytes, Base64.NO_WRAP)
    override fun decode(text: String): ByteArray = Base64.decode(text, Base64.NO_WRAP)
}
