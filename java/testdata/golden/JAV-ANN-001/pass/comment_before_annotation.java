// java-kind: library

package com.example;

/** Holder. */
public class CommentBeforeAnnotation {
    /* kept */ @Deprecated
    public void first() {
    }

    /** Second. */ @Deprecated
    public void second() {
    }
}
