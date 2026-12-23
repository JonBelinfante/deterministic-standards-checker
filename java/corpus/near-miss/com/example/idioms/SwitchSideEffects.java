// java-kind: library
// A library with switches whose arms do more than return or assign, so they stay as they are.

package com.example.idioms;

import java.util.ArrayList;
import java.util.List;

/**
 * Chooses names and keeps a note of each choice.
 */
public final class SwitchSideEffects {

  private final List<String> notes = new ArrayList<>();

  /**
   * Gives the weight of an event and notes it.
   *
   * @param event open or close
   * @return the weight of the event
   */
  public int recordEvent(String event) {
    switch (event) {
      case "open" -> {
        notes.add("opened");
        return 1;
      }
      case "close" -> {
        notes.add("closed");
        return 2;
      }
      default -> {
        notes.add("other");
        return 0;
      }
    }
  }

  /**
   * Selects a label for a kind and notes the choice.
   *
   * @param kind 0 for none, 1 for one, another number for many
   * @return the label
   */
  public String selectLabel(int kind) {
    String label;
    switch (kind) {
      case 0 -> {
        label = "none";
        notes.add("none chosen");
      }
      case 1 -> {
        label = "single";
        notes.add("single chosen");
      }
      default -> {
        label = "many";
        notes.add("many chosen");
      }
    }
    return label;
  }

  /**
   * Gives the notes made so far.
   *
   * @return a copy of the notes
   */
  public List<String> getNotes() {
    return List.copyOf(notes);
  }
}
