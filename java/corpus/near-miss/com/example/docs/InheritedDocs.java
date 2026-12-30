// java-kind: library
// A library enum with documentation that is inherited: constants, an override and inheritDoc.

package com.example.docs;

import java.util.Locale;
import java.util.function.Function;

/**
 * The ways a title can be written.
 */
public enum InheritedDocs implements Function<String, String> {
  PLAIN,
  UPPER,
  LOWER;

  /** {@inheritDoc} */
  public String apply(String text) {
    return switch (this) {
      case PLAIN -> text;
      case UPPER -> text.toUpperCase(Locale.ROOT);
      case LOWER -> text.toLowerCase(Locale.ROOT);
    };
  }

  @Override
  public String toString() {
    return describeName();
  }

  /// Gives the name of the constant with only its first letter in capitals.
  private String describeName() {
    String text = name();
    return text.substring(0, 1) + text.substring(1).toLowerCase(Locale.ROOT);
  }
}
