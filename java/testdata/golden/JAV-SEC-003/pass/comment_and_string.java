// java-kind: library

package com.example;

public class CommentAndString {
    // Not new ObjectInputStream(in).
    /* Nor new ObjectInputStream(in). */
    public String text() {
        return "new ObjectInputStream(in)";
    }
}
