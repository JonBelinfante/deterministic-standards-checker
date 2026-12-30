// java-kind: library
// A library with a method of exactly 4 returns, and an equals with 5, which is exempt.

package com.example.methods;

import java.util.Objects;

/**
 * A labelled status code.
 */
public final class FourReturns {

  private static final int SMALL_LIMIT = 100;

  private final int code;
  private final String label;

  /**
   * Creates a labelled code.
   *
   * @param code the code
   * @param label the label
   */
  public FourReturns(int code, String label) {
    this.code = code;
    this.label = label;
  }

  /**
   * Describes the size of the code.
   *
   * @return negative, zero, small or large
   */
  public String describeCode() {
    if (code < 0) {
      return "negative";
    }
    if (code == 0) {
      return "zero";
    }
    if (code < SMALL_LIMIT) {
      return "small";
    }
    return "large";
  }

  @Override
  public boolean equals(Object other) {
    if (this == other) {
      return true;
    }
    if (other == null) {
      return false;
    }
    if (getClass() != other.getClass()) {
      return false;
    }
    FourReturns that = (FourReturns) other;
    if (code != that.code) {
      return false;
    }
    return label.equals(that.label);
  }

  @Override
  public int hashCode() {
    return Objects.hash(code, label);
  }
}
