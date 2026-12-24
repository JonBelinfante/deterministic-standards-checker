// java-kind: library

package com.example;

public class InterfaceExtends {
    interface Base {
        void handle(String a);
    }

    interface Handler extends Base {
    }

    Handler make() {
        return new Handler() {
            @Override
            public void handle(String a) {
            }
        };
    }
}
