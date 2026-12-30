// java-kind: library

package com.example;

public class CommentOnlyLine {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
            // ignored
        }
    }
}
