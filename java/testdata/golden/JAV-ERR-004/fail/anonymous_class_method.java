// java-kind: library

package com.example;

public class AnonymousClassMethod {
    public Object build() {
        return new Object() {
            void run() throws Exception {
            }
        };
    }
}
