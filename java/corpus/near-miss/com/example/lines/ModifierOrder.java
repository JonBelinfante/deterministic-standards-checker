// java-kind: library
// A library whose modifiers follow the order of the Java Language Specification.

package com.example.lines;

import java.util.concurrent.atomic.AtomicInteger;

/**
 * Hands out ticket numbers, and shows the order of modifiers.
 */
public final class ModifierOrder {

  /** The number of tickets that may be open at once. */
  public static final int MAX_OPEN = 8;

  private static final AtomicInteger LAST = new AtomicInteger();

  private volatile boolean closed;

  /** A kind of ticket. */
  public abstract static sealed class Ticket permits Plain, Reserved {}

  /** A ticket that nobody extends. */
  public static final class Plain extends Ticket {}

  /** A ticket that other code may extend. */
  public static non-sealed class Reserved extends Ticket {}

  /**
   * Gives the next ticket number.
   *
   * @return a number that is not given twice
   */
  public static int getNextNumber() {
    return takeNumber();
  }

  /**
   * Closes the desk, so that no ticket is handed out.
   */
  public void closeDesk() {
    closed = true;
  }

  /**
   * Tells whether the desk is closed.
   *
   * @return true after {@link #closeDesk()}
   */
  public boolean isClosed() {
    return closed;
  }

  private static synchronized int takeNumber() {
    int next = LAST.get() + 1;
    LAST.set(next);
    return next;
  }
}
