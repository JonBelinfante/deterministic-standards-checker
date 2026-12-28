// java-kind: library
// A library with the key of a cipher written in the source.

package com.example.sec;

import java.nio.charset.StandardCharsets;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

/**
 * Gives the key that session cookies are encrypted with.
 */
public final class Sec001KeyInSource {

  /**
   * Creates the key.
   *
   * @return the key
   */
  public static SecretKey createKey() {
    return new SecretKeySpec("example-key-0016".getBytes(StandardCharsets.UTF_8), "AES");
  }
}
