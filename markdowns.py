markdown1 = """
<style>

.stApp [data-testid="stHeader"],
.stApp [data-testid="stToolbar"] {
    background: transparent;
}

.hero,
.card,
.table-head,
.table-row {
    border-radius: 22px;
    backdrop-filter: blur(14px);
}

.hero {
    padding: 1.1rem 1.2rem;
    margin-bottom: 1rem;
}

.hero h1 {
    margin: 0;
    font-size: 2rem;
}

.hero p {
    margin: 0.25rem 0 0;
}

.card {
    padding: 1rem;
    margin-bottom: .8rem;
}

.logbox {
    border-radius: 16px;
    padding: 1rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: .88rem;
    line-height: 1.45;
    white-space: pre-wrap;
    border: 1px solid rgba(96, 165, 250, 0.20);
}

.stApp .stTextInput input,
.stApp .stTextArea textarea,
.stApp .stSelectbox div,
.stApp .stButton button {
    border-radius: 14px !important;
}

.table-head {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr 1.4fr;
    gap: .75rem;
    padding: .75rem 1rem;
    margin-top: .25rem;
    margin-bottom: .65rem;
    font-weight: 700;
}

.table-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr 1.4fr;
    gap: .75rem;
    align-items: center;
    padding: .7rem 1rem;
    margin-bottom: .65rem;
}

.table-row .name {
    font-weight: 700;
}

.table-row .cell,
.table-head div {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

</style>
"""

markdown2 = """
<style>

.stApp [data-testid="stHeader"],
.stApp [data-testid="stToolbar"] {
    background: transparent;
}

.stApp .stTextInput input,
.stApp .stTextArea textarea,
.stApp .stSelectbox div,
.stApp .stRadio,
.stApp .stButton button {
    border-radius: 14px !important;
}

.table-head {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr 1.4fr;
    gap: .75rem;
    padding: .75rem 1rem;
    margin-top: .25rem;
    margin-bottom: .65rem;
    border-radius: 16px;
    font-weight: 700;
}

.table-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr 1.4fr;
    gap: .75rem;
    align-items: center;
    padding: .7rem 1rem;
    margin-bottom: .65rem;
    border-radius: 16px;
}

.table-row .name {
    font-weight: 700;
}

.table-row .cell,
.table-head div {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

</style>
"""