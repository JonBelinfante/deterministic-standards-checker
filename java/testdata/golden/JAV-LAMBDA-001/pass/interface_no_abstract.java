// java-kind: library

package com.example;

public class InterfaceNoAbstract {
    interface Handler {
        default String describe() {
            return "handler";
        }
    }

    Handler make() {
        return new Handler() {
            @Override
            public String describe() {
                return "other";
            }
        };
    }
}
