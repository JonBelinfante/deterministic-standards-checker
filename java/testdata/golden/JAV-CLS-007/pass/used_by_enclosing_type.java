// java-kind: library

package com.example;

public class UsedByEnclosingType {
    int read(Inner inner) {
        return inner.secret;
    }

    static class Inner {
        private int secret;
    }
}
