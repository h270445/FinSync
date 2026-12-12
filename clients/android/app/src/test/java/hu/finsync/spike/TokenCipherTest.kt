package hu.finsync.spike

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.util.Base64
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey

/** The stored format of the encrypted API token, with an ordinary AES key instead of the Keystore. */
class TokenCipherTest {
    private val key: SecretKey = KeyGenerator.getInstance("AES").apply { init(256) }.generateKey()
    private val cipher = TokenCipher({ key }, JavaBase64)
    private val token = "fs_" + "A".repeat(43)

    @Test
    fun aTokenComesBackUnchanged() {
        assertEquals(token, cipher.decrypt(cipher.encrypt(token)))
    }

    @Test
    fun theStoredTextNeverContainsTheTokenAndDiffersEachTime() {
        val first = cipher.encrypt(token)
        val second = cipher.encrypt(token)
        assertFalse(first.contains("fs_"))
        assertNotEquals(first, second) // A fresh IV every time.
    }

    @Test
    fun anotherKeyOrADamagedValueGivesNothing() {
        val other = TokenCipher({ KeyGenerator.getInstance("AES").apply { init(256) }.generateKey() }, JavaBase64)
        val stored = cipher.encrypt(token)
        assertNull(other.decrypt(stored))
        val raw = Base64.getDecoder().decode(stored)
        raw[raw.size - 1] = (raw[raw.size - 1].toInt() xor 1).toByte()
        assertNull(cipher.decrypt(Base64.getEncoder().encodeToString(raw)))
        for (broken in listOf("", "not base64 !", "AQ==", "AgwAAAAAAAAAAAAAAAAA")) {
            assertNull(broken, cipher.decrypt(broken))
        }
    }
}

object JavaBase64 : Base64Codec {
    override fun encode(bytes: ByteArray): String = Base64.getEncoder().encodeToString(bytes)
    override fun decode(text: String): ByteArray = Base64.getDecoder().decode(text)
}
