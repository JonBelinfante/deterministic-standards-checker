// java-kind: library

package com.example;

public class NestedClassesPrivateConstructor {
    protected static final class First {
        private final String name;

        private First(String name) {
            this.name = name;
        }

        public String name() {
            return name;
        }
    }

    private static final class Second {
        private final int count;

        private Second(int count) {
            this.count = count;
        }

        public int count() {
            return count;
        }
    }
}
