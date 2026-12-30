// java-kind: library

package com.example;

public class PublicOverloadCallsPrivate {
    public void log(String text) {
        log(text, 1);
    }

    private void log(String text, int times) {}
}
