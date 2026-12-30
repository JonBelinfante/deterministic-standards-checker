// java-kind: library

package com.example;

public class FileInterfaceDeclaredLater {
    Handler make() {
        return new Handler() {
            @Override
            public void handle(String a) {
            }
        };
    }

    interface Handler {
        void handle(String a);
    }
}
