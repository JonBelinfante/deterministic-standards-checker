// java-kind: library

package com.example;

import java.util.function.ObjLongConsumer;

public class IfaceObjLongConsumer {
    ObjLongConsumer<String> make() {
        return new ObjLongConsumer<String>() {
            @Override
            public void accept(String a, long b) {
            }
        };
    }
}
