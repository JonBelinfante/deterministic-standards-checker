// java-kind: library
// A library with a long literal that ends in a lower-case l.

package com.example.lay;

import java.time.Duration;

/**
 * Gives the time out of a connection.
 */
public final class Lay010LowerCaseL {

  private static final long TIMEOUT_MILLIS = 5000l;

  /**
   * Gives the time out of a connection.
   *
   * @return the time out
   */
  public static Duration getTimeout() {
    return Duration.ofMillis(TIMEOUT_MILLIS);
  }
}
