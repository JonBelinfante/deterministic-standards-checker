// java-kind: library

package com.example;

public class AnonymousClassBody {
    Object make() {
        return new Object() {
            void run() { };
        };
    }
}
