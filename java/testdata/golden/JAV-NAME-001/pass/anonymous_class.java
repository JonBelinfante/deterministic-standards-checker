// java-kind: library

package com.example;

public class AnonymousClass {
    private final Object task = new Object() {
        @Override
        public String toString() {
            return "task";
        }
    };
}
