// java-kind: library
// A library with annotations that share a line in the places where the standard allows it.

package com.example.annotations;

import java.util.List;
import java.util.Objects;
import org.jspecify.annotations.Nullable;

/**
 * Looks labels up, and remembers the last key it was asked for.
 */
public final class InlineAnnotations {

  /**
   * A place that labels come from.
   */
  public interface LabelSource {

    /**
     * Finds a label.
     *
     * @param key the key of the label
     * @return the label, or null if there is none
     */
    @Nullable String findLabel(String key);
  }

  /**
   * A label with a note.
   *
   * @param text the text of the label
   * @param note the note, or null if there is none
   */
  public record NotedLabel(String text, @Nullable String note) {
  }

  private final LabelSource source;
  @Nullable private String lastKey;

  /**
   * Creates a lookup.
   *
   * @param source the place that labels come from
   */
  public InlineAnnotations(LabelSource source) {
    this.source = source;
  }

  /**
   * Describes a key by its label.
   *
   * @param key the key
   * @param fallback the text to use if there is no label, or null to use the key
   * @return the label, the fallback or the key
   */
  public String describeKey(String key, @Nullable String fallback) {
    lastKey = key;
    String label = source.findLabel(key);
    if (label == null) {
      return Objects.requireNonNullElse(fallback, key);
    }
    return label;
  }

  /**
   * Finds the last key that was described.
   *
   * @return the key, or null if none was
   */
  public @Nullable String findLastKey() {
    return lastKey;
  }

  /**
   * Adds the same text to each note.
   *
   * @param text the text of the labels
   * @param notes the notes, where null stands for no note
   * @return a label for each note
   */
  public List<NotedLabel> createLabels(String text, List<@Nullable String> notes) {
    return notes.stream().map(note -> new NotedLabel(text, note)).toList();
  }
}
