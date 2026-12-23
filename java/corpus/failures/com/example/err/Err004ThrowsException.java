// java-kind: library
// A library with a method that declares throws Exception.

package com.example.err;

import java.util.concurrent.Callable;

/**
 * Loads names from sources that can fail.
 */
public final class Err004ThrowsException {

  /**
   * Loads a name from a source.
   *
   * @param source the source of the name
   * @return the name
   * @throws Exception if the source fails
   */
  public static String loadName(Callable<String> source) throws Exception {
    return source.call();
  }
}
