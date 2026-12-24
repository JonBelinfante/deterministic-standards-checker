// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Supplier;

public class AnonymousMethodOtherType {
    public List<Object> make() {
        Supplier<Object> none = new Supplier<>() {
            @Override
            public Object get() {
                return null;
            }
        };
        return List.of(none);
    }

    public List<Object> local() {
        class Holder {
            Object value() {
                return null;
            }
        }
        return List.of(new Holder());
    }
}
