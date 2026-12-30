// java-kind: library

package com.example;

/** Holder. */
public class CommentAfterAnnotation {
    /** Runs. */
    @Deprecated // legacy
    @Beta /* beta */
    @Named("run") // named
    public void run() {
    }
}
