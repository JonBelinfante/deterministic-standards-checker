// java-kind: library
// A library with lambdas that are fine: a call of an overloaded method, and x -> x.name().

package com.example.lambdas;

import java.util.List;

/**
 * Adjusts numbers and lists the names of entries.
 */
public final class OverloadedReference {

  private static final int DEFAULT_FACTOR = 3;

  /**
   * A named entry.
   *
   * @param name the name
   * @param size the size
   */
  public record Entry(String name, int size) {}

  /**
   * Adjusts each value by the default factor.
   *
   * @param values the values
   * @return the adjusted values
   */
  public List<Integer> adjustAll(List<Integer> values) {
    return values.stream().map(value -> adjustValue(value)).toList();
  }

  /**
   * Lists the names of entries.
   *
   * @param entries the entries
   * @return the names, in order
   */
  public List<String> listNames(List<Entry> entries) {
    return entries.stream().map(x -> x.name()).toList();
  }

  private static int adjustValue(int value) {
    return adjustValue(value, DEFAULT_FACTOR);
  }

  private static int adjustValue(int value, int factor) {
    return value * factor;
  }
}
