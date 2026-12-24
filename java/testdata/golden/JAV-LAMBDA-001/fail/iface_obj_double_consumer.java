// java-kind: library

package com.example;

import java.util.function.ObjDoubleConsumer;

public class IfaceObjDoubleConsumer {
    ObjDoubleConsumer<String> make() {
        return new ObjDoubleConsumer<String>() {
            @Override
            public void accept(String a, double b) {
            }
        };
    }
}
