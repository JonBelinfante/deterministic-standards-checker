// java-kind: library

package com.example;

/** Holder. */
public class FieldAnnotation {
    @Inject private Dep dep;

    @Deprecated @Beta int count;
}
