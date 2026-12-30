// java-kind: library
// A library whose long literals end in an upper-case L, and a name that ends in Long.

package com.example.lines;

/**
 * Judges elapsed times in milliseconds.
 */
public final class LongLiteralUpper {

  private static final long TIMEOUT_MILLIS = 10L;
  private static final long MAX_AGE_MILLIS = 5_000L;
  private static final long NANOS_PER_MILLI = 1_000_000L;

  /**
   * Gives the time between two moments.
   *
   * @param start the first moment, in milliseconds
   * @param end the second moment, in milliseconds
   * @return the milliseconds from the first to the second
   */
  public static long getElapsed(long start, long end) {
    return end - start;
  }

  /**
   * Tells whether an elapsed time is past the timeout.
   *
   * @param elapsedLong the elapsed time, in milliseconds
   * @return true if the time is longer than the timeout
   */
  public static boolean isExpired(long elapsedLong) {
    return elapsedLong > TIMEOUT_MILLIS;
  }

  /**
   * Tells whether an age has reached the largest age allowed.
   *
   * @param age the age, in milliseconds
   * @return true if the age is at the limit or over it
   */
  public static boolean isStale(long age) {
    return age >= MAX_AGE_MILLIS;
  }

  /**
   * Converts milliseconds to nanoseconds.
   *
   * @param millis the time in milliseconds
   * @return the time in nanoseconds
   */
  public static long toNanos(long millis) {
    return millis * NANOS_PER_MILLI;
  }
}
