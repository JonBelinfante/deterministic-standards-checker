// java-kind: library
// A library with a switch over every constant of its own enum, and a default as well.

package com.example.idiom;

/**
 * Writes the labels of priorities.
 */
public final class Idiom006DefaultOnFullEnum {

  /**
   * The priorities of a task.
   */
  public enum Priority {
    LOW,
    MEDIUM,
    HIGH
  }

  /**
   * Gives the label of a priority.
   *
   * @param priority the priority
   * @return the label
   */
  public static String describePriority(Priority priority) {
    return switch (priority) {
      case LOW -> "low";
      case MEDIUM -> "medium";
      case HIGH -> "high";
      default -> "unknown";
    };
  }
}
