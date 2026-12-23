// java-kind: library
// A library with a local variable whose name has a letter that is not ASCII.

package com.example.name;

/**
 * Formats the tickets of a queue.
 */
public final class Name008NonAsciiName {

  /**
   * Formats the ticket for a place in the queue.
   *
   * @param sequence the place in the queue
   * @return the ticket text
   */
  public static String formatTicket(int sequence) {
    String numéro = "N" + sequence;
    return "Ticket " + numéro;
  }

  /**
   * Formats the ticket for the next place in the queue.
   *
   * @param sequence the place in the queue now
   * @return the ticket text
   */
  public static String formatNextTicket(int sequence) {
    return formatTicket(sequence + 1);
  }
}
