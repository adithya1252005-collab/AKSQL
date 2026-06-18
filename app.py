from flask import Flask, render_template, request
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

current_file = None


@app.route("/")
def home():

    return render_template(
        "index.html",
        result="",
        filename=current_file
    )


@app.route("/run", methods=["POST"])
def run():

    global current_file

    file = request.files.get("file")
    query = request.form["query"].strip()

    # Save uploaded file
    if file and file.filename != "":

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(filepath)

        current_file = file.filename


    if current_file:

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            current_file
        )

        # CSV support
        if filepath.endswith(".csv"):

            df = pd.read_csv(filepath)

        # Excel support
        elif filepath.endswith(".xlsx") or filepath.endswith(".xls"):

                df = pd.read_excel(filepath, header=1)

    # Clean column names
                df.columns = (
                df.columns.astype(str)
                .str.strip()
                .str.replace(" ", "", regex=False)
    )

    # Remove empty rows
                df = df.dropna(how="all")

                print(df.columns.tolist())

        else:

            return render_template(
                "index.html",
                result="Unsupported File",
                filename=current_file
            )

        query_upper = query.upper()

        # Dynamic table name
        table_name = current_file.split(".")[0]
        table_name = table_name.replace(
            " ",
            "_"
        ).upper()

        # SELECT *
        if query_upper == f"SELECT * FROM {table_name}":

            result_df = df


        # MAX
        elif query_upper.startswith(
            "SELECT MAX("
        ):

            column = query.split(
                "("
            )[1].split(
                ")"
            )[0].strip()

            max_value = df[column].max()

            result = f"""
            <h3>MAX({column}) = {max_value}</h3>
            """

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # MIN
        elif query_upper.startswith(
            "SELECT MIN("
        ):

            column = query.split(
                "("
            )[1].split(
                ")"
            )[0].strip()

            min_value = df[column].min()

            result = f"""
            <h3>MIN({column}) = {min_value}</h3>
            """

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # SUM
        elif query_upper.startswith(
            "SELECT SUM("
        ):

            column = query.split(
                "("
            )[1].split(
                ")"
            )[0].strip()

            sum_value = df[column].sum()

            result = f"""
            <h3>SUM({column}) = {sum_value}</h3>
            """

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # AVG
        elif query_upper.startswith(
            "SELECT AVG("
        ):

            column = query.split(
                "("
            )[1].split(
                ")"
            )[0].strip()

            avg_value = df[column].mean()

            result = f"""
            <h3>AVG({column}) = {avg_value}</h3>
            """

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # COUNT
        elif query_upper == "SELECT COUNT(*)":

            count_value = len(df)

            result = f"""
            <h3>COUNT(*) = {count_value}</h3>
            """

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # WHERE
        elif query_upper.startswith(
            f"SELECT * FROM {table_name} WHERE"
        ):

            condition = query.split(
                "WHERE"
            )[1].strip()

            column = condition.split(
                "="
            )[0].strip()

            value = condition.split(
                "="
            )[1].strip()

            result_df = df[
                df[column].astype(str)
                == value
            ]


        # ORDER BY
        elif "ORDER BY" in query_upper:

            order_part = query_upper.split(
                "ORDER BY"
            )[1].strip()

            if "DESC" in order_part:

                column = order_part.replace(
                    "DESC",
                    ""
                ).strip()

                result_df = df.sort_values(
                    by=column,
                    ascending=False
                )

            else:

                column = order_part.replace(
                    "ASC",
                    ""
                ).strip()

                result_df = df.sort_values(
                    by=column,
                    ascending=True
                )


        # INSERT
        elif query_upper.startswith(
            f"INSERT INTO {table_name} VALUES"
        ):

            values_part = query.split(
                "VALUES"
            )[1].strip()

            values_part = values_part.strip(
                "("
            ).strip(
                ")"
            )

            values = [
                x.strip()
                for x in values_part.split(",")
            ]

            new_row = pd.DataFrame(
                [values],
                columns=df.columns
            )

            df = pd.concat(
                [df, new_row],
                ignore_index=True
            )

            df.to_csv(
                filepath,
                index=False
            )

            result = "<h3>1 Row Inserted</h3>"

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # DELETE
        elif query_upper.startswith(
            f"DELETE FROM {table_name} WHERE"
        ):

            condition = query.split(
                "WHERE"
            )[1].strip()

            column = condition.split(
                "="
            )[0].strip()

            value = condition.split(
                "="
            )[1].strip()

            df = df[
                df[column].astype(str)
                != value
            ]

            df.to_csv(
                filepath,
                index=False
            )

            result = "<h3>Row Deleted</h3>"

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # UPDATE
        elif query_upper.startswith(
            f"UPDATE {table_name} SET"
        ):

            set_part = query.split(
                "SET"
            )[1].split(
                "WHERE"
            )[0].strip()

            where_part = query.split(
                "WHERE"
            )[1].strip()

            set_column = set_part.split(
                "="
            )[0].strip()

            set_value = set_part.split(
                "="
            )[1].strip()

            where_column = where_part.split(
                "="
            )[0].strip()

            where_value = where_part.split(
                "="
            )[1].strip()

            df.loc[
                df[
                    where_column
                ].astype(str)
                == where_value,
                set_column
            ] = set_value

            df.to_csv(
                filepath,
                index=False
            )

            result = "<h3>Row Updated</h3>"

            return render_template(
                "index.html",
                result=result,
                filename=current_file
            )


        # SELECT specific columns
        elif query_upper.startswith(
            "SELECT "
        ) and f"FROM {table_name}" in query_upper:

            columns_part = query.split(
                "FROM"
            )[0]

            columns_part = columns_part.replace(
                "SELECT",
                ""
            ).strip()

            columns = [
                col.strip()
                for col in columns_part.split(",")
            ]

            result_df = df[columns]


        else:

            return render_template(
                "index.html",
                result="Invalid Query",
                filename=current_file
            )


        result = result_df.to_html(
            classes="table",
            index=False
        )


    else:

        result = "Please upload a file"


    return render_template(
        "index.html",
        result=result,
        filename=current_file
    )


@app.route("/remove")
def remove():

    global current_file

    current_file = None

    return render_template(
        "index.html",
        result="",
        filename=""
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)