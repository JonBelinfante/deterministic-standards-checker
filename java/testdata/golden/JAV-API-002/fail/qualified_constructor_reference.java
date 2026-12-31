// java-kind: library

package com.example;

import java.util.Date;
import java.util.function.Supplier;

public class QualifiedConstructorReference {
    public void run(Date date) {
        Supplier<Object> maker = java.util.Date::new;
    }
}
