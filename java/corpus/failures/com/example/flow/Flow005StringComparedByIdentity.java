// java-kind: library
// A library that compares a string with a literal by ==.

package com.example.flow;

/**
 * Reads commands typed by a user.
 */
public final class Flow005StringComparedByIdentity {

  /**
   * Tells whether a command asks the program to stop.
   *
   * @param command the command that was typed
   * @return true if the command is stop
   */
  public static boolean isStopCommand(String command) {
    return command == "stop";
  }
}
