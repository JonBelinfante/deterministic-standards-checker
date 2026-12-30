// java-kind: library

package com.example;

public class AnnotatedOverloadCallsPrivate {
    @Deprecated
    private void log(String text) {
        log(text, 1);
    }

    private void log(String text, int times) {}
}
