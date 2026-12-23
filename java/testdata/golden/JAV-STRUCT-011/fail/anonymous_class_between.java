// java-kind: library

package com.example;

public class AnonymousClassBetween {
    Object make() {
        return new Object() {
            void show(int value) {
            }

            void hide() {
            }

            void show(String value) {
            }
        };
    }
}
