// java-kind: library

package com.example;

public class AnonymousClassOverride {
    Object create() {
        return new Base() {
            @Override
            void payload(String text) {
            }
        };
    }
}
