// java-kind: library
// A library that makes a digest with MD5.

package com.example.sec;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

/**
 * Makes short fingerprints of documents.
 */
public final class Sec002WeakDigest {

  /**
   * Makes the fingerprint of a document.
   *
   * @param document the text of the document
   * @return the fingerprint, in hexadecimal
   * @throws NoSuchAlgorithmException if the platform does not have the algorithm
   */
  public static String createFingerprint(String document) throws NoSuchAlgorithmException {
    MessageDigest digest = MessageDigest.getInstance("MD5");
    byte[] hash = digest.digest(document.getBytes(StandardCharsets.UTF_8));
    return HexFormat.of().formatHex(hash);
  }
}
