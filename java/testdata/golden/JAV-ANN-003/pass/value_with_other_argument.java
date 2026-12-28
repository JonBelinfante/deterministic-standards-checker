// java-kind: library

package com.example;

/** Holder. */
public class ValueWithOtherArgument {
    /** Runs. */
    @Named(value = "run", priority = 1)
    @Task(priority = 1, value = "run")
    public void run() {
    }
}
