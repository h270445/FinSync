package hu.finsync.spike

import java.security.GeneralSecurityException
import javax.crypto.Cipher
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * AES-GCM with a fresh random IV per value; the stored text is Base64 of `version | IV | ciphertext+tag`.
 * Separate from the Keystore so the format can be tested on the JVM with an ordinary key.
 */
class TokenCipher(
    private val key: () -> SecretKey,
    private val base64: Base64Codec,
) {
    fun encrypt(plain: String): String {
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, key()) // The provider picks a random 12-byte IV.
        val iv = cipher.iv
        val sealed = cipher.doFinal(plain.toByteArray(Charsets.UTF_8))
        return base64.encode(byteArrayOf(VERSION, iv.size.toByte()) + iv + sealed)
    }

    /** The token, or null when the value is damaged or was sealed with another key. */
    fun decrypt(stored: String): String? = try {
        val raw = base64.decode(stored)
        require(raw.size > 2 && raw[0] == VERSION)
        val ivLength = raw[1].toInt()
        require(ivLength in 12..16 && raw.size > 2 + ivLength)
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(TAG_BITS, raw, 2, ivLength))
        String(cipher.doFinal(raw, 2 + ivLength, raw.size - 2 - ivLength), Charsets.UTF_8)
    } catch (_: GeneralSecurityException) {
        null
    } catch (_: IllegalArgumentException) {
        null
    }

    private companion object {
        const val TRANSFORMATION = "AES/GCM/NoPadding"
        const val TAG_BITS = 128
        const val VERSION: Byte = 1
    }
}

/** Base64 behind an interface, because android.util.Base64 is not available in JVM unit tests. */
interface Base64Codec {
    fun encode(bytes: ByteArray): String
    fun decode(text: String): ByteArray
}
