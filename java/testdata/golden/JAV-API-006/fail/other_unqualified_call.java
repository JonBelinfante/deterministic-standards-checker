// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class OtherUnqualifiedCall {
    public void run(Method accessor) {
        helper();
        accessor.setAccessible(true);
    }

    private void helper() {
    }
}
