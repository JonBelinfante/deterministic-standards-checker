// java-kind: library

package com.example;

public class NestedPublicPrivateConstructor {
    public static final class Entry {
        private final String name;

        private Entry(String name) {
            this.name = name;
        }

        public String name() {
            return name;
        }
    }
}
