from typing import List, Dict

import requests
import pandas as pd


def fetch_comments(api_url: str, post_id: int) -> List[Dict]:
    """
    지정된 게시글 ID에 해당하는 댓글 데이터를 API로부터 조회한다.

    :param api_url: 댓글 API의 기본 URL
    :param post_id: 댓글을 조회할 게시글 ID
    :return: 댓글 정보를 담은 딕셔너리 리스트
    """
    params = {"postId": post_id}
    response = requests.get(api_url, params=params)
    response.raise_for_status()
    return response.json()


def convert_to_dataframe(comments: List[Dict]) -> pd.DataFrame:
    """
    댓글 데이터 리스트를 pandas DataFrame으로 변환한다.

    :param comments: 댓글 정보를 담은 딕셔너리 리스트
    :return: 댓글 데이터가 담긴 pandas DataFrame
    """
    return pd.DataFrame(comments)


def save_dataframe_to_csv(
    dataframe: pd.DataFrame,
    file_path: str,
) -> None:
    """
    pandas DataFrame을 CSV 파일로 저장한다.

    :param dataframe: 저장할 pandas DataFrame
    :param file_path: 생성할 CSV 파일 경로
    """
    dataframe.to_csv(file_path, index=False, encoding="utf-8-sig")


def main() -> None:
    """
    프로그램의 실행 진입점으로,
    댓글 데이터를 조회하고 DataFrame으로 변환한 후
    CSV 파일로 저장하고 상위 5행을 출력한다.
    """
    api_url = "https://jsonplaceholder.typicode.com/comments"
    post_id = 1
    output_file_path = "comments_sample.csv"

    comments_data = fetch_comments(api_url, post_id)
    comments_df = convert_to_dataframe(comments_data)

    save_dataframe_to_csv(comments_df, output_file_path)

    print(comments_df.head())


if __name__ == "__main__":
    main()
