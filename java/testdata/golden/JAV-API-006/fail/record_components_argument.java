// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class RecordComponentsArgument {
    public void run(Reader reader, Class<?> type, Method accessor) {
        reader.getRecordComponents(type);
        accessor.setAccessible(true);
    }
}
