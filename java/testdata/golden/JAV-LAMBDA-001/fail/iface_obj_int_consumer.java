// java-kind: library

package com.example;

import java.util.function.ObjIntConsumer;

public class IfaceObjIntConsumer {
    ObjIntConsumer<String> make() {
        return new ObjIntConsumer<String>() {
            @Override
            public void accept(String a, int b) {
            }
        };
    }
}
