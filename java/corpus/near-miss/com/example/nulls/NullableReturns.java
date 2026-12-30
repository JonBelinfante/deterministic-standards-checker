// java-kind: library
// A library with null returns that are fine: @Nullable, @Override, lambdas, and a test of a name.

package com.example.nulls;

import java.util.Map;
import java.util.Optional;
import java.util.function.Function;
import java.util.function.Supplier;
import org.jspecify.annotations.Nullable;

/**
 * Looks labels up in a map, and says in its signatures where a result can be null.
 */
public final class NullableReturns implements Supplier<String> {

  private final Map<String, String> labels;

  /**
   * Creates a lookup.
   *
   * @param labels the labels by key
   */
  public NullableReturns(Map<String, String> labels) {
    this.labels = labels;
  }

  /**
   * Looks a label up.
   *
   * @param key the key
   * @return the label, or null if there is none
   */
  @Nullable
  public String findLabel(String key) {
    if (labels.isEmpty()) {
      return null;
    }
    return labels.get(key);
  }

  @Override
  public String get() {
    if (labels.isEmpty()) {
      return null;
    }
    return labels.values().iterator().next();
  }

  /**
   * Finds the label of a key, with its white space removed.
   *
   * @param key the key
   * @return the stripped label, or nothing if there is no label or it is blank
   */
  public Optional<String> findStrippedLabel(String key) {
    return Optional.ofNullable(labels.get(key)).map(text -> {
      if (text.isBlank()) {
        return null;
      }
      return text.strip();
    });
  }

  /**
   * Describes the label of a key.
   *
   * @param key the key
   * @return the label with its white space removed, or none
   */
  public String describeKey(String key) {
    String label = labels.get(key);
    return label != null ? label.strip() : "none";
  }

  /**
   * Makes a function that strips a text, and gives null for a blank one.
   *
   * @return the function
   */
  public Function<String, String> createStripper() {
    return text -> {
      if (text.isBlank()) {
        return null;
      }
      return text.strip();
    };
  }
}
