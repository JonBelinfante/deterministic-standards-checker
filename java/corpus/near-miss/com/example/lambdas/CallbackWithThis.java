// java-kind: library
// A library with anonymous classes that are not lambdas: one uses this, one has two methods.

package com.example.lambdas;

import java.util.Comparator;
import java.util.List;

/**
 * Makes callbacks and orderings.
 */
public final class CallbackWithThis {

  /**
   * Makes a task that reports itself when it runs.
   *
   * @param name the name of the task
   * @param messages the list that takes the report
   * @return the task
   */
  public Runnable createTask(String name, List<String> messages) {
    return new Runnable() {
      @Override
      public void run() {
        messages.add(name + " runs as " + this);
      }
    };
  }

  /**
   * Makes an order that puts short texts first.
   *
   * @return the order
   */
  public Comparator<String> createOrder() {
    return new Comparator<>() {
      @Override
      public int compare(String left, String right) {
        return left.length() - right.length();
      }

      @Override
      public String toString() {
        return "by length";
      }
    };
  }
}
