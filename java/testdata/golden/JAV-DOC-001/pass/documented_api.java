// java-kind: library

package com.example;

/** Holds a name. */
public class DocumentedApi {
    /** The name. */
    public String name;

    /**
     * Creates the holder.
     *
     * @param name the name
     */
    public DocumentedApi(String name) {
        this.name = name;
    }

    /**
     * Returns the name.
     *
     * @return the name
     */
    protected String name() {
        return name;
    }
}
