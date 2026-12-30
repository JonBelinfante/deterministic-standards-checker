// java-kind: library

package com.example;

public class QualifiedInterface {
    interface Handler {
        void handle(String a);
    }

    Handler make() {
        return new QualifiedInterface.Handler() {
            @Override
            public void handle(String a) {
            }
        };
    }
}
