// java-kind: library

package com.example;

import java.util.Vector;
import java.util.function.Supplier;

public class ConstructorReferenceNotJudged {
    public void run() {
        Supplier<Object> maker = Vector::new;
    }
}
