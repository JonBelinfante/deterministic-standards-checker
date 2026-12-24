// java-kind: library

package com.example;

import java.util.Date;
import java.util.function.Supplier;

public class ConstructorReference {
    public void run() {
        Supplier<Object> maker = Date::new;
    }
}
