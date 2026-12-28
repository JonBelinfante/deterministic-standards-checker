// java-kind: library

package com.example;

/** Holder. */
public class ValueOfAnyKind {
    /** First. */
    @Named(value = Names.RUN)
    public void first() {
    }

    /** Second. */
    @Named(value = 1 + 2)
    public void second() {
    }

    /** Third. */
    @Named(value = String.class)
    public void third() {
    }
}
