// java-kind: library

package com.example;

public class AnonymousClassMethod {
    Object create() {
        return new Object() {
            void work(int x) {
            }
        };
    }
}
