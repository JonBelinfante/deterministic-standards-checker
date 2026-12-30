// java-kind: library
// A library with a method whose name contains main but is not main.

package com.example.main;

import java.util.Queue;

/**
 * Handles queued commands until a stop command arrives.
 */
public final class MainLoop {

  private static final String STOP = "stop";

  private final Queue<String> commands;

  /**
   * Creates a loop over a queue of commands.
   *
   * @param commands the commands, taken from the head of the queue
   */
  public MainLoop(Queue<String> commands) {
    this.commands = commands;
  }

  /**
   * Takes commands from the queue until the stop command or the end of the queue.
   *
   * @return how many commands were handled, not counting the stop command
   */
  public int runMainLoop() {
    int handled = 0;
    String command = commands.poll();
    while (command != null && !STOP.equals(command)) {
      handled++;
      command = commands.poll();
    }
    return handled;
  }
}
