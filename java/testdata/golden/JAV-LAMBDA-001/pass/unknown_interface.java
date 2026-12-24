// java-kind: library

package com.example;

public class UnknownInterface {
    Handler make() {
        return new Handler() {
            @Override
            public void handle(String a) {
            }
        };
    }
}
