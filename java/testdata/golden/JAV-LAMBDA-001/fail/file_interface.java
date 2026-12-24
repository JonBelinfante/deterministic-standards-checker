// java-kind: library

package com.example;

public class FileInterface {
    interface Handler {
        void handle(String a);
    }

    Handler make() {
        return new Handler() {
            @Override
            public void handle(String a) {
            }
        };
    }
}
