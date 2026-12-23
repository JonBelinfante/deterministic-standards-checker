// java-kind: library
// A library with a lambda that only passes its parameter to Integer.parseInt.

package com.example.lambda;

import java.util.List;

/**
 * Converts lists of text to numbers.
 */
public final class Lambda002ParseAsLambda {

  /**
   * Reads each text as a whole number.
   *
   * @param texts the texts to read
   * @return the numbers, in the same order
   */
  public static List<Integer> parseNumbers(List<String> texts) {
    return texts.stream().map(text -> Integer.parseInt(text)).toList();
  }
}
