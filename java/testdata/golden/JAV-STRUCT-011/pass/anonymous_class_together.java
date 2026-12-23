// java-kind: library

package com.example;

public class AnonymousClassTogether {
    Object make() {
        return new Object() {
            void show(int value) {
            }

            void show(String value) {
            }
        };
    }
}
