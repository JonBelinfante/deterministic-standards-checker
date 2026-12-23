// java-kind: library
// A library with a class that declares equals and does not declare hashCode.

package com.example.cls;

/**
 * A product code, such as the code printed on a label.
 */
public final class Cls005EqualsWithoutHashCode {

  private final String code;

  /**
   * Creates a product code.
   *
   * @param code the text of the code
   */
  public Cls005EqualsWithoutHashCode(String code) {
    this.code = code;
  }

  @Override
  public boolean equals(Object other) {
    return other instanceof Cls005EqualsWithoutHashCode that && code.equals(that.code);
  }
}
