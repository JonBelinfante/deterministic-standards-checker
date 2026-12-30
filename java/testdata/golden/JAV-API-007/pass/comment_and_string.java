// java-kind: library

package com.example;

public class CommentAndString {
    // System.out.println("hidden");
    /* System.err.printf("%s", text); */
    public String run() {
        return "System.out.println(text); error.printStackTrace(System.err);";
    }
}
