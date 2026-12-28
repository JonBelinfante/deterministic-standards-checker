// java-kind: library

package com.example;

public class CommentAndStringNotAUse {
    private int hidden;

    // The field hidden is not read here.
    /* hidden */
    String label() {
        return "hidden";
    }
}
