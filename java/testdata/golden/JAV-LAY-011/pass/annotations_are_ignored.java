// java-kind: library

package com.example;

public class AnnotationsAreIgnored {
    @Override
    public String toString() {
        return "";
    }

    public @Deprecated static void show() {
    }

    @Deprecated public static void run() {
    }
}
