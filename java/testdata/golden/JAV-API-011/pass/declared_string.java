// java-kind: library

package com.example;

public class DeclaredString {
    public Object run(Object name) {
        return String.format("user " + name);
    }

    private static final class String {
        static Object format(Object pattern) {
            return pattern;
        }
    }
}
