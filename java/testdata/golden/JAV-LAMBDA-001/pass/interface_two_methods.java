// java-kind: library

package com.example;

public class InterfaceTwoMethods {
    interface Handler {
        void handle(String a);

        void close();
    }

    Handler make() {
        return new Handler() {
            @Override
            public void handle(String a) {
            }

            @Override
            public void close() {
            }
        };
    }
}
