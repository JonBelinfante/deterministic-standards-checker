// java-kind: library

package com.example;

/** Holder. */
public class ElementsOfAnyKind {
    /** Runs. */
    @Secured(roles = {String.class})
    @Secured(groups = {1})
    @Secured(kinds = {Kind.FIRST})
    public void run() {
    }
}
