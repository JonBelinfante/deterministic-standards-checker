// java-kind: library
// A library that keeps the state of a work item in a string and tests it by text.

package com.example.poor;

import java.util.List;

/**
 * Describes work items by the text of their status.
 */
public final class StringlyTyped {

  private StringlyTyped() {}

  /**
   * Finds the label of a status.
   *
   * @param status the status: new, open, blocked or closed
   * @return the label, or "unknown" if the status is not one of the four
   */
  public static String findLabel(String status) {
    String label = "unknown";
    if (status.equals("new")) {
      label = "New item";
    } else if (status.equals("open")) {
      label = "Open item";
    } else if (status.equals("blocked")) {
      label = "Blocked item";
    } else if (status.equals("closed")) {
      label = "Closed item";
    }
    return label;
  }

  /**
   * Tells whether a status is the closed one.
   *
   * @param status the status
   * @return true if the status is closed
   */
  public static boolean isDone(String status) {
    return status == "closed";
  }

  /**
   * Describes a status, with its label if asked.
   *
   * @param status the status
   * @param verbose whether to add the label
   * @return the description
   */
  public static String describeStatus(String status, boolean verbose) {
    if (verbose) {
      return status + " (" + findLabel(status) + ")";
    }
    return status;
  }

  /**
   * Joins the labels of statuses.
   *
   * @param statuses the statuses
   * @return the labels, separated by commas
   */
  public static String joinLabels(List<String> statuses) {
    StringBuffer joined = new StringBuffer();
    for (String status : statuses) {
      joined.append(findLabel(status)).append(", ");
    }
    return joined.toString();
  }

  /**
   * Gives the text that explains the statuses.
   *
   * @return the help text
   */
  public static String helpText() {
    return "Status is new, open, blocked or closed\n"
        + "Write it in lower case\n"
        + "Do not shorten it";
  }
}
