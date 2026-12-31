// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class RecordComponentsUnqualified {
    public void run(Method accessor) {
        getRecordComponents();
        accessor.setAccessible(true);
    }

    private void getRecordComponents() {
    }
}
