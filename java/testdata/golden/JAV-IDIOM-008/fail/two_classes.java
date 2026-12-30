// java-kind: library

package com.example;

public class TwoClasses {
    static final class First {
        private final String name;

        First(String name) {
            this.name = name;
        }

        String name() {
            return name;
        }
    }

    static final class Second {
        private final int count;

        Second(int count) {
            this.count = count;
        }

        int count() {
            return count;
        }
    }
}
